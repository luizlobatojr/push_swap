/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_split_args.c                                  :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 08:08:33 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 10:41:11 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static void	print_tokens(char **tokens)
{
	int	i;

	if (!tokens)
	{
		printf("Falha na alocacao\n");
		return ;
	}
	i = 0;
	while (tokens[i])
	{
		printf("tokens[%d] = %s\n", i, tokens[i]);
		i++;
	}
	printf("Total: %d\n", i);
}

int	main(void)
{
	char	**tokens;

	tokens = ft_split_args("10 20 30 40");
	print_tokens(tokens);
	ft_free_tokens(tokens);
	printf("\n");
	tokens = ft_split_args("  10   -20  30  ");
	print_tokens(tokens);
	ft_free_tokens(tokens);
	printf("\n");
	tokens = ft_split_args("   ");
	print_tokens(tokens);
	ft_free_tokens(tokens);
	return (0);
}
