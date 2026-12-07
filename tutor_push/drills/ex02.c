/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ex02.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/07 10:27:38 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/07 11:14:47 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

/*Arquivo : drills/ex02.c
Saída   : cada argumento (sem argv[0]) em uma linha, na ordem recebida.
          Sem argumentos: nenhuma saída*/

#include <unistd.h>
#include <stdio.h>

void	ft_putstr(char *str);

int	main(int argc, char **argv)
{
	int	i;

	i = 1;
	while (i < argc)
	{
		printf("%s\n", argv[i]);
		i++;
	}
	// printf("Recebidos: %d\n", argc - 1);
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
	write(1, "\n", 1);
}

