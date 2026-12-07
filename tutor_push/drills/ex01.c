/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ex01.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/07 10:27:38 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/07 10:48:47 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

/*Arquivo : drills/ex01.c (programa independente, com main; pode usar printf)
Saída   : "Recebidos: N\n", onde N é a quantidade de argumentos (sem o nome
          do programa).*/

#include <unistd.h>
#include <stdio.h>

void	ft_putstr(char *str);

int	main(int argc, char **argv)
{
	(void)argv;
	printf("Recebidos: %d\n", argc - 1);
	return (0);
}

void	ft_putstr(char *str)
{
	int	i;

	i = 0;
	while (str[i] != '\0')
	{
		write(1, &str[i], 1);
		i++;
	}
}

